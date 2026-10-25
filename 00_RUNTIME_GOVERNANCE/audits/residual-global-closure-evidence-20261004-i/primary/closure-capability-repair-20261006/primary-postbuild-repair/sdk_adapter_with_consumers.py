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


def install_consumers(runtime, context):
    """Install bounded read accessors on this SDK instance, never global files.

    The frozen Root caller performs configure first. Existing functions remain
    unmodified for queues without the additive field. No generic retry is used.
    This glue is a candidate: historical-engine publication needs its separate
    Root exact handover contract before production use.
    """
    ctl = configure(runtime, context)
    original_load = runtime.load_queue
    original_handler = runtime.handler_argv
    original_exit = runtime.current_profile_exit_gate
    def handler(queue, task_id, queue_path=None, **kwargs):
        value = consumer_view(runtime, queue)
        return original_handler(value, task_id, queue_path, **kwargs)
    def load(path):
        value = original_load(path)
        if FIELD in value:
            ctl.validate(value)
        return value
    def exit_gate(queue_path, project):
        raw = load(queue_path)
        if FIELD not in raw:
            return original_exit(queue_path, project)
        active = raw[FIELD].get('active_attempt')
        if not isinstance(active, dict) or active.get('task_id') != 'VERIFY-RUNTIME-PARITY':
            raise runtime.QueueError('postbuild parity active attempt missing')
        view = ctl.view(raw, 'VERIFY-RUNTIME-PARITY')
        record = view['tasks']['VERIFY-RUNTIME-PARITY']
        value = view['tasks']['VERIFY-POST-FRESH-MEMORY-SETTLEMENT']['result']['memory_settlement']
        if record['status'] != 'RUNNING' or record['lease'] is None:
            raise runtime.QueueError('postbuild active record required')
        package = runtime.validate_current_profile_zip(view, value)
        return {**runtime.selected_exit_fields(view,value), 'scope':'current-profile-v8',
                'raw_memory_parity':value['after']['raw_memory_parity'],
                'raw_memory_diff':value['after']['raw_diff'],
                'raw_difference_count':value['after']['raw_difference_count'],
                'raw_diff_sha256':value['after']['raw_diff_sha256'],
                'actor_attribution':'unknown','package':package,'memory_mutation_authority':False}
    runtime.handler_argv = handler
    runtime.load_queue = load
    runtime.current_profile_exit_gate = exit_gate
    return ctl


def effective_verify_aggregate(runtime, queue):
    ctl=controller(runtime)
    ctl.validate(queue)
    view=ctl.view(queue)
    ids=('VERIFY-POST-SESSION-AGENT-REGISTRY-DISCOVERY','VERIFY-BUILD-CURRENT-PACKAGE',
         'VERIFY-RUNTIME-PARITY','VERIFY-RESTORE','VERIFY-PACKAGE-FRESHNESS','VERIFY-CHECKSUM','VERIFY-RELEASE')
    statuses={task:view['tasks'].get(task,{}).get('status') for task in ids}
    if any(status != 'SUCCEEDED' for status in statuses.values()):
        raise runtime.QueueError('postbuild aggregate requires actual effective seven successes')
    return {'effective_required7':statuses,'original_failure_preserved':
            queue['tasks']['VERIFY-RUNTIME-PARITY']['status']=='FAILED',
            'raw_memory_parity':queue[FIELD]['settlement']['after']['raw_memory_parity'],
            'global_accepted':False,'public_distribution_accepted':False}
