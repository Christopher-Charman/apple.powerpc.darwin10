/* This file is used by autoheader to add items to expat_config.h.in */

@BOTTOM@

/* Evaluate after configure's endian macros, including universal slices. */
#if defined(WORDS_BIGENDIAN) || defined(__BIG_ENDIAN__)
#define XML_BYTE_ORDER 21
#elif defined(AP_UNKNOWN_BYTE_ORDER)
#define XML_BYTE_ORDER 0
#else
#define XML_BYTE_ORDER 12
#endif

#define XML_NS
#define XML_DTD

#define XML_CONTEXT_BYTES 1024

#ifndef HAVE_MEMMOVE
#ifdef HAVE_BCOPY
#define memmove(d,s,l) bcopy((s),(d),(l))
#else
#define memmove(d,s,l) ;punting on memmove;
#endif

#endif
