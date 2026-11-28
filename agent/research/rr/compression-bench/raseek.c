/* Measure random-access read cost on one corpus file.
 * lz4: independent 256 KiB blocks + an index (the shape LZ4F_resumeFrame exposes).
 * zstd: one frame, no block index -> any byte costs decode-from-start.
 * Times 200 random 4 KiB windows. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <lz4.h>
#include <zstd.h>

static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec/1e9;}

int main(int argc,char**argv){
  if(argc<2){fprintf(stderr,"usage: %s FILE\n",argv[1]);return 2;}
  FILE*f=fopen(argv[1],"rb");if(!f){perror("open");return 1;}
  fseek(f,0,SEEK_END);long n=ftell(f);fseek(f,0,SEEK_SET);
  unsigned char*buf=malloc(n);if(fread(buf,1,n,f)!=(size_t)n){fprintf(stderr,"read\n");return 1;}fclose(f);

  const int BS=256*1024, WIN=4096, NOBS=200;
  int nb=(n+BS-1)/BS;
  int*cn=malloc(sizeof(int)*nb); long*off=malloc(sizeof(long)*nb);
  unsigned char**blk=malloc(sizeof(void*)*nb);
  long total=0;
  for(int i=0;i<nb;i++){
    int len=(n-i*BS<BS)?(int)(n-i*BS):BS;
    blk[i]=malloc(LZ4_compressBound(len));
    cn[i]=LZ4_compress_default((char*)buf+i*BS,(char*)blk[i],len,LZ4_compressBound(len));
    if(cn[i]<=0){fprintf(stderr,"lz4 fail\n");return 1;}
    off[i]=total;total+=cn[i];
  }
  unsigned char*out=malloc(BS+WIN);

  /* lz4 seek: decode one block */
  double t0=now();long sink=0;
  for(int k=0;k<NOBS;k++){
    int i=(int)((double)rand()/RAND_MAX*(nb-1));
    int len=(n-i*BS<BS)?(int)(n-i*BS):BS;
    int d=LZ4_decompress_safe((char*)blk[i],(char*)out,cn[i],BS);
    if(d!=len){fprintf(stderr,"lz4 dec %d!=%d\n",d,len);return 1;}
    sink+=out[d/2];
  }
  double lz4_seek=(now()-t0)/NOBS*1e3;
  /* lz4: whole file for reference */
  t0=now();
  for(int i=0;i<nb;i++){int len=(n-i*BS<BS)?(int)(n-i*BS):BS;LZ4_decompress_safe((char*)blk[i],(char*)out,cn[i],BS);}
  double lz4_full=(now()-t0)*1e3;

  /* zstd: compress, then a random byte costs decode from frame start */
  size_t zb=ZSTD_compressBound(n);void*zc=malloc(zb);
  size_t zcsz=ZSTD_compress(zc,zb,buf,n,3);
  unsigned char*dout=malloc(n);
  int reps=3; t0=now();
  for(int r=0;r<reps;r++){size_t d=ZSTD_decompress(dout,n,zc,zcsz);if(ZSTD_isError(d)){fprintf(stderr,"zstd %s\n",ZSTD_getErrorName(d));return 1;}}
  double zstd_full=(now()-t0)/reps*1e3;

  printf("{\"file\":\"%s\",\"bytes\":%ld,\"blocks\":%d,\"lz4_ratio\":%.3f,\"zstd3_ratio\":%.3f,"
         "\"lz4_seek_window_ms\":%.3f,\"lz4_full_decode_ms\":%.2f,\"zstd_full_decode_ms\":%.2f,"
         "\"zstd_mean_byte_read_ms\":%.2f,\"lz4_read_amplification\":%.3f,\"sink\":%ld}\n",
         argv[1],n,nb,(double)n/total,(double)n/zcsz,lz4_seek,lz4_full,zstd_full,zstd_full/2.0,
         (double)total/n,(long)sink);
  return 0;
}
