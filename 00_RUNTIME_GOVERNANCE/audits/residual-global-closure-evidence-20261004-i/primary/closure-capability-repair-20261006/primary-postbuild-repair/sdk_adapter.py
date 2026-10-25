"""Small additive SDK accessors. Requires an independently frozen Root caller."""
from pathlib import Path
from postbuild_resume import FIELD, PostbuildResume, sha


def configure(runtime, context):
    # The caller verifies mode0600 context file bytes against its independent
    # --root-context-sha256, and overrides authorization_sha256 from a separate
    # --authorization-sha256 before calling. Queue packets never call configure.
    runtime.POSTBUILD_CONTROLLER = PostbuildResume(runtime, context)
    return runtime.POSTBUILD_CONTROLLER


def controller(runtime):
    value = getattr(runtime, 'POSTBUILD_CONTROLLER', None)
    if value is None:
        raise runtime.QueueError('postbuild Root caller context absent')
    return value


def consumer_view(runtime, queue):
    if FIELD not in queue:
        return queue
    return controller(runtime).view(queue)


def rebind(runtime, path, revision, pre_sha256):
    ctl = controller(runtime)
    if Path(path) != ctl.path:
        raise runtime.QueueError('postbuild exact Queue path drift')
    def operation(queue):
        candidate = ctl.rebind(queue, pre_sha256)
        queue[FIELD] = candidate[FIELD]
        runtime.append_event(queue, 'POSTBUILD_METADATA_REBOUND', None,
                             'new stable metadata epoch; original failure preserved')
    return runtime.mutate(path, revision, operation, expected_queue_sha256=pre_sha256)[0]


def attempt(runtime, path, task_id, revision, pre_sha256, final_result=None):
    ctl = controller(runtime)
    if Path(path) != ctl.path:
        raise runtime.QueueError('postbuild exact Queue path drift')
    def operation(queue):
        candidate, stdout, stderr = ctl.attempt(queue, task_id, final_result=final_result)
        queue[FIELD] = candidate[FIELD]
        runtime.append_event(queue, 'POSTBUILD_VERIFY_ATTEMPT', task_id,
            'new epoch attempt=' + str(len(queue[FIELD]['attempts']))
            + '; outcome=' + queue[FIELD]['attempts'][-1]['status'])
        return stdout, stderr
    # The existing SDK lock spans the attempt. No original task/lease is reset.
    # Returned raw stdio must be persisted at Root's approved private destination.
    return runtime.mutate(path, revision, operation, expected_queue_sha256=pre_sha256)
