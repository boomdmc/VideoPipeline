// Windows opens stdout in text mode, which turns every 0x0A byte of a raw video
// frame into 0x0D 0x0A. Force binary mode. Added to the compile line with
// clang++ -include, so the engine's own sources stay unchanged.
#ifdef _WIN32
#include <cstdio>
#include <fcntl.h>
#include <io.h>
static const int binary_stdout_ = _setmode(_fileno(stdout), _O_BINARY);
#endif
