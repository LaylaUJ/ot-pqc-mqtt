// Mosquitto v5 plugin API. Only accounts for events and adds the Phase 8 CPU load.
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <mosquitto/broker.h>
struct mosquitto_opt;
static double freq, phases[80][4];
static int count,received,connects,busy,used;
static struct {char id[32],type[32];long serial;} peers[512];
static void *(*serial_of)(void*),*(*pubkey)(void*);
static long (*serial_num)(void*);
static const char *(*typename_of)(void*);
static void (*release_cert)(void*);
static double nowms(void){LARGE_INTEGER v;QueryPerformanceCounter(&v);return v.QuadPart/freq;}
static void loadplan(void){
 FILE *f=fopen("phases.bin","rb");count=0;
 if(f){count=(int)fread(phases,sizeof(phases[0]),80,f);fclose(f);}
 received=connects=busy=0;
}
static void snapshot(void){
 FILE *f=fopen("observed.txt","w");if(!f)return;
 fprintf(f,"%d %d %d\n",received,connects,busy);
 for(int i=0;i<used;i++)fprintf(f,"%s %ld %s\n",peers[i].id,peers[i].serial,peers[i].type);
 fclose(f);used=0;
}
static int observe(int event,void *data,void *user){
 const int opening=event==MOSQ_EVT_CONNECT;
 struct mosquitto_evt_message *m=data;
 struct mosquitto *c=opening?((struct mosquitto_evt_connect*)data)->client:m->client;
 const char *id=mosquitto_client_id(c), *cn=mosquitto_client_username(c);
 if(!id||!cn)return 0;
 if(!opening && !strcmp(cn,"operator") && !strcmp(id,"operator")){
  if(!strcmp(m->topic,"lab/plan"))loadplan();
  if(!strcmp(m->topic,"lab/read"))snapshot();
  return 0;
 }
 double t=nowms();
 for(int i=0;i<count;i++)if(t>=phases[i][0]&&t<phases[i][1]){
  if(opening)connects++;
  double cost=phases[i][opening?2:3];
  if(cost>0){busy++;while(nowms()<t+cost){}}
  break;
 }
 if(!opening){if(!strcmp(m->topic,"bg"))received++;return 0;}
 if(id[0]=='d' && used<512){
  void *cert=mosquitto_client_certificate(c);
  if(cert){
   snprintf(peers[used].id,32,"%s",strcmp(cn,id)?"mismatch":id);
   peers[used].serial=serial_num(serial_of(cert));
   snprintf(peers[used].type,32,"%s",typename_of(pubkey(cert)));
   release_cert(cert);used++;
  }
 }
 return 0;
}
__declspec(dllexport) int mosquitto_plugin_version(int n,const int *v){for(int i=0;i<n;i++)if(v[i]==5)return 5;return -1;}
__declspec(dllexport) int mosquitto_plugin_init(mosquitto_plugin_id_t *id,void **ud,struct mosquitto_opt *opts,int n){
 LARGE_INTEGER f;QueryPerformanceFrequency(&f);freq=f.QuadPart/1000.0;
 HMODULE lib=GetModuleHandleA("libcrypto-3-x64.dll");if(!lib)return 1;
 #define LOAD(a,b) a=(void*)GetProcAddress(lib,b);if(!a)return 1;
 LOAD(serial_of,"X509_get_serialNumber")
 LOAD(serial_num,"ASN1_INTEGER_get")
 LOAD(pubkey,"X509_get0_pubkey")
 LOAD(typename_of,"EVP_PKEY_get0_type_name")
 LOAD(release_cert,"X509_free")
 return mosquitto_callback_register(id,MOSQ_EVT_CONNECT,observe,NULL,NULL)||mosquitto_callback_register(id,MOSQ_EVT_MESSAGE_IN,observe,NULL,NULL);
}
__declspec(dllexport) int mosquitto_plugin_cleanup(void *u,struct mosquitto_opt *o,int n){return 0;}

