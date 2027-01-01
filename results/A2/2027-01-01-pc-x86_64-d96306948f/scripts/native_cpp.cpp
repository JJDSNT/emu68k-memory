/* Original small native C++ construction/allocation contract, not a full SDK suite. */
#include <aros/debug.h>
#include <exec/types.h>
static unsigned destroyed;
struct Value { unsigned v; explicit Value(unsigned n):v(n){} ~Value(){++destroyed;} };
int main() {
    Value *p=new Value(42); bool ok=p&&p->v==42;
    delete p; ok=ok&&destroyed==1;
    bug("A2_NATIVE_CPP value=42 destroyed=%lu verdict=%s\n",(unsigned long)destroyed,ok?"PASS":"FAIL");
    return ok?0:20;
}
