/* Independent exhaustive reference: direct pair counting and actual exchanges.
 * Does not implement the proposed formula or use Python-generated cases. */
#include <stdio.h>
#include <string.h>
struct count { long cases, violations, uphill; } c[3];
static int a[7], used[7], records;
static int inv(int n) { int s=0; for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) s += a[i]>a[j]; return s; }
static void count(int n, int dup) {
    if(dup) { int seen[3]={0}; int distinct=0; for(int i=0;i<n;i++) if(!seen[a[i]]++) distinct++; if(distinct==n) return; }
    int before=inv(n);
    for(int i=0;i<n;i++) for(int j=i+1;j<n;j++) if(a[i]>a[j]) {
        int t=a[i]; a[i]=a[j]; a[j]=t; int delta=inv(n)-before; t=a[i]; a[i]=a[j]; a[j]=t;
        if(records) { printf("%d:",dup); for(int h=0;h<n;h++) printf("%d",a[h]); printf(":%d:%d:%d\n",i,j,delta); }
        int k=dup?2:(j==i+1?0:1); c[k].cases++; c[k].violations+=delta!=-1; c[k].uphill+=delta>=0;
    }
}
static void gen(int n, int pos, int dup) {
    if(pos==n) { count(n,dup); return; }
    for(int v=0;v<(dup?3:n);v++) if(dup || !used[v]) { a[pos]=v; if(!dup) used[v]=1; gen(n,pos+1,dup); if(!dup) used[v]=0; }
}
int main(int argc, char **argv) {
    records=argc==2 && strcmp(argv[1],"--records")==0;
    if(argc>1 && !records) return 2;
    for(int n=2;n<=7;n++) gen(n,0,0);
    for(int n=2;n<=6;n++) gen(n,0,1);
    if(records) return 0;
    const char *names[]={"adjacent","nonadjacent","duplicate_domain"};
    printf("{"); for(int i=0;i<3;i++) printf("%s\"%s\":{\"cases\":%ld,\"violates_minus_one\":%ld,\"uphill_or_flat\":%ld}",i?",":"",names[i],c[i].cases,c[i].violations,c[i].uphill); puts("}");
    return 0;
}
