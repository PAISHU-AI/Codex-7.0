import runpy,sys
p=sys.argv[1]
sys.argv=[p]
def trace(frame,event,arg):
 if event=='call' and frame.f_code.co_name=='main' and frame.f_code.co_filename==p:
  print('ACTUAL_MAIN_DISPATCH_BEFORE_BODY');raise SystemExit(37)
 return trace
sys.settrace(trace);runpy.run_path(p,run_name='__main__')
