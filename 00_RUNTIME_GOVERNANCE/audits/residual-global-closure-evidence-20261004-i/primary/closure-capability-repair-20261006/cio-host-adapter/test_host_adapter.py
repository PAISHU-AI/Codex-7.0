import unittest
from host_adapter import *

class ContractTests(unittest.TestCase):
    def setUp(self):
        self.d = {"name":"mcp__computer_history__computer_history_status", "description":"read status; exec tool declaration: args: {}"}
        self.a = {"tool_name":self.d["name"],"arguments":{},"descriptor_sha256":digest(self.d),"purpose":"capture_status","decision":"approved","mutation_authority":False}
    def test_prepare_bound_read(self):
        p=prepare_request(self.d,"capture_status",{},self.a,digest(self.a));self.assertEqual(p.arguments,{});self.assertFalse(p.mutation_authority)
    def test_raw_memory_unavailable(self):
        self.assertEqual(assess_capability(self.d,"raw_memory_reconciliation")["status"],"unavailable")
    def test_raw_memory_cannot_prepare(self):
        with self.assertRaisesRegex(CapabilityError,"no_supported_raw_memory"):
            prepare_request(self.d,"raw_memory_reconciliation",{},self.a,digest(self.a))
    def test_schema_missing(self):
        self.d["description"]="status";
        with self.assertRaisesRegex(CapabilityError,"schema_missing"):assess_capability(self.d,"capture_status")
    def test_unknown_tool(self):
        self.d["name"]="memory/export"
        with self.assertRaisesRegex(CapabilityError,"tool_not_allowlisted"):assess_capability(self.d,"capture_status")
    def test_write_tool(self):
        self.d["name"]="mcp__computer_history__computer_history_update_settings"
        with self.assertRaises(CapabilityError):assess_capability(self.d,"capture_status")
    def test_file_path_as_transport(self):
        self.d["name"]="file:///Users/private/.codex/MEMORY.md"
        with self.assertRaises(CapabilityError):assess_capability(self.d,"capture_status")
    def test_arbitrary_userselector(self):
        with self.assertRaisesRegex(CapabilityError,"arguments_must_be_empty"):prepare_request(self.d,"capture_status",{"user_id":"other"},self.a,digest(self.a))
    def test_forged_authority(self):
        with self.assertRaisesRegex(CapabilityError,"independent_authorization"):prepare_request(self.d,"capture_status",{},self.a,"0"*64)
    def test_permission_expansion(self):
        self.a["mutation_authority"]=True
        with self.assertRaisesRegex(CapabilityError,"approval_target"):prepare_request(self.d,"capture_status",{},self.a,digest(self.a))
    def test_wrong_purpose(self):
        with self.assertRaisesRegex(CapabilityError,"purpose_tool"):assess_capability(self.d,"own_account_identity")
    def test_descriptor_drift(self):
        self.d["description"]+="changed"
        with self.assertRaisesRegex(CapabilityError,"approval_target"):prepare_request(self.d,"capture_status",{},self.a,digest(self.a))
    def test_drop_activity_paths(self):
        x=sanitize_capture_status({"status":"running","eventStreamRootPath":"private","recentActivityPath":"secret","eventCount":3,"title":"private"});self.assertEqual(x,{"status":"running","response_type":"object","paths_retained":False,"eventCount":3})
    def test_invalid_state_count(self):
        self.assertEqual(sanitize_capture_status({"status":"active","eventCount":True,"segmentCount":-1}),{"status":"unknown","response_type":"object","paths_retained":False})
    def test_identity_no_values(self):
        x=sanitize_identity_shape({"email":"secret@example.com","id":"secret","token":"secret"});self.assertNotIn("secret",str(x));self.assertFalse(x["oauth_scopes_verified"])
    def test_nonobject_response(self):
        self.assertEqual(sanitize_capture_status("private"),{"status":"unknown","response_type":"str","paths_retained":False})
if __name__=="__main__":unittest.main()
