# ==========================================================
# Projet      : Eidolon
# Organisation: Eidolon Core Technologies (ECT)
# Fichier     : dcgm_probe.py
# Description : Read-only embedded DCGM capability probe in disposable sandbox
# Standard    : Eidolon Presentation Standard v1
# ==========================================================
import json,time,traceback,os
import dcgm_structs as S,dcgm_agent as A,dcgm_fields as F,dcgmvalue
def emit(kind,data): print(json.dumps({"kind":kind,"data":data}),flush=True)
wanted={"GPU-a7716f02-4fbb-b36c-8b0c-2ec78c75be75","GPU-c9d9173f-6303-6998-7a60-a379b9a0d60b"}
h=None
try:
 S._dcgmInit('/opt/dcgm/usr/lib/x86_64-linux-gnu')
 A.dcgmInit()
 h=A.dcgmStartEmbedded(S.DCGM_OPERATION_MODE_AUTO)
 ids=A.dcgmGetAllDevices(h)
 emit('discovery_ids',ids)
 selected=[]
 for gpu in ids:
  try:
   attrs=A.dcgmGetDeviceAttributes(h,gpu)
   info={'gpu':gpu,'uuid':attrs.identifiers.uuid,'name':attrs.identifiers.deviceName}
   emit('device',info)
   if info['uuid'] in wanted: selected.append(gpu)
  except Exception as e:emit('device_error',{'gpu':gpu,'error':str(e)})
 assert len(selected)==2, 'Expected exactly the two V100 UUIDs'
 entities=[S.c_dcgmGroupEntityPair_t(F.DCGM_FE_GPU,i) for i in selected]
 fields=[140,150,155,311,449]
 for rep in range(3):
  values=A.dcgmEntitiesGetLatestValues(h,entities,fields,S.DCGM_FV_FLAG_LIVE_DATA)
  rows=[]
  for v in values:
   typ=chr(v.fieldType)
   raw=v.value.dbl if typ=='d' else v.value.i64
   blank=(dcgmvalue.DCGM_FP64_IS_BLANK(raw) if typ=='d' else dcgmvalue.DCGM_INT64_IS_BLANK(raw))
   rows.append({'gpu':v.entityId,'field':v.fieldId,'status':v.status,'type':typ,'raw':raw,'value':None if blank or v.status else raw,'valid':not blank and v.status==0,'timestamp_us':v.ts})
  emit('basic_sample',{'rep':rep,'rows':rows})
  time.sleep(1)
 for gpu in selected:
  try:
   m=A.dcgmProfGetSupportedMetricGroups(h,gpu)
   emit('profiling_groups',{'gpu':gpu,'groups':[{'major':g.majorId,'minor':g.minorId,'fields':list(g.fieldIds[:g.numFieldIds])} for g in m.metricGroups[:m.numMetricGroups]]})
  except Exception as e:emit('profiling_unavailable',{'gpu':gpu,'error':str(e),'code':getattr(e,'value',None)})
 group=A.dcgmGroupCreate(h,S.DCGM_GROUP_EMPTY,'eidolon-readonly-probe')
 for gpu in selected:A.dcgmGroupAddDevice(h,group,gpu)
 for field in [1002,1004,1005,1011,1012]:
  fg=None;watch=False
  try:
   fg=A.dcgmFieldGroupCreate(h,[field],'probe-'+str(field))
   A.dcgmWatchFields(h,group,fg,1000000,5,5);watch=True
   time.sleep(2)
   A.dcgmUpdateAllFields(h,1)
   values=A.dcgmEntitiesGetLatestValues(h,entities,[field],0)
   rows=[]
   for v in values:
    typ=chr(v.fieldType);raw=v.value.dbl if typ=='d' else v.value.i64
    blank=dcgmvalue.DCGM_FP64_IS_BLANK(raw) if typ=='d' else dcgmvalue.DCGM_INT64_IS_BLANK(raw)
    rows.append({'gpu':v.entityId,'field':v.fieldId,'status':v.status,'raw':raw,'value':None if blank or v.status else raw,'valid':not blank and v.status==0,'timestamp_us':v.ts})
   emit('profiling_sample',{'field':field,'rows':rows})
  except Exception as e:emit('profiling_watch_unavailable',{'field':field,'error':str(e),'code':getattr(e,'value',None)})
  finally:
   if watch:A.dcgmUnwatchFields(h,group,fg)
   if fg is not None:A.dcgmFieldGroupDestroy(h,fg)
 A.dcgmGroupDestroy(h,group)
 emit('complete',True)
except Exception as e:
 emit('fatal',{'error':str(e),'traceback':traceback.format_exc()})
 raise
finally:
 if h is not None:A.dcgmStopEmbedded(h)
 A.dcgmShutdown()
