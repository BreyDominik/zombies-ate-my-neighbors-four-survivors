#include "camera_mode.h"
#include <math.h>
#include <math.h>
#include <stdio.h>
typedef bool (*TestFn)(void);
typedef struct { const char *name; TestFn fn; } Test;
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"FAIL %s:%d: %s\n",__FILE__,__LINE__,#x); return false; } } while (0)
static const CameraModeConfig cfg={10.0,7.0,3u,2u};
static bool waits_for_enter_confirmation(void) {
  CameraModeController c; CameraMode m;
  CHECK(camera_mode_init(&c,&cfg,CAMERA_MODE_SHARED)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,11.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,12.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,13.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SPLIT);
  return true;
}
static bool waits_for_return_confirmation(void) {
  CameraModeController c; CameraMode m;
  CHECK(camera_mode_init(&c,&cfg,CAMERA_MODE_SPLIT)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,6.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SPLIT);
  CHECK(camera_mode_update(&c,&cfg,5.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  return true;
}
static bool hysteresis_prevents_threshold_chatter(void) {
  CameraModeController c; CameraMode m;
  CHECK(camera_mode_init(&c,&cfg,CAMERA_MODE_SHARED)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,10.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,7.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,10.5,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,7.5,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  return true;
}
static bool interrupted_condition_resets_counter(void) {
  CameraModeController c; CameraMode m;
  CHECK(camera_mode_init(&c,&cfg,CAMERA_MODE_SHARED)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,11.0,&m)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,10.0,&m)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,11.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,11.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,11.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SPLIT);
  return true;
}
static bool validates_config_and_metrics(void) {
  CameraModeController c; CameraMode m;
  const CameraModeConfig bad={7.0,10.0,1u,1u};
  const CameraModeConfig negative={-1.0,0.0,1u,1u};
  CHECK(camera_mode_init(&c,&bad,CAMERA_MODE_SHARED)==CAMERA_MODE_ERROR_INVALID_CONFIG);
  CHECK(camera_mode_init(&c,&negative,CAMERA_MODE_SHARED)==CAMERA_MODE_ERROR_INVALID_CONFIG);
  CHECK(camera_mode_init(&c,&cfg,CAMERA_MODE_SHARED)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,-1.0,&m)==CAMERA_MODE_ERROR_INVALID_METRIC);
  CHECK(camera_mode_update(&c,&cfg,NAN,&m)==CAMERA_MODE_ERROR_INVALID_METRIC);
  CHECK(camera_mode_init(NULL,&cfg,CAMERA_MODE_SHARED)==CAMERA_MODE_ERROR_NULL_ARGUMENT);
  return true;
}
static bool zero_and_equal_thresholds_are_stable(void) {
  CameraModeController c; CameraMode m;
  CHECK(camera_mode_init(&c,&cfg,CAMERA_MODE_SHARED)==CAMERA_MODE_OK);
  CHECK(camera_mode_update(&c,&cfg,0.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  CHECK(camera_mode_update(&c,&cfg,10.0,&m)==CAMERA_MODE_OK && m==CAMERA_MODE_SHARED);
  return true;
}
int main(void) {
  const Test tests[]={{"waits_for_enter_confirmation",waits_for_enter_confirmation},
    {"waits_for_return_confirmation",waits_for_return_confirmation},
    {"hysteresis_prevents_threshold_chatter",hysteresis_prevents_threshold_chatter},
    {"interrupted_condition_resets_counter",interrupted_condition_resets_counter},
    {"validates_config_and_metrics",validates_config_and_metrics},
    {"zero_and_equal_thresholds_are_stable",zero_and_equal_thresholds_are_stable}};
  size_t i,passed=0u;
  for(i=0;i<sizeof tests/sizeof tests[0];++i) if(tests[i].fn()){++passed;printf("[PASS] %s\n",tests[i].name);}
  printf("%zu/%zu tests passed.\n",passed,sizeof tests/sizeof tests[0]);
  return passed==sizeof tests/sizeof tests[0]?0:1;
}
