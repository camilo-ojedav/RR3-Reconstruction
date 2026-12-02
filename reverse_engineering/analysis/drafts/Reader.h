#pragma once
#include <cstdint>
#include <cstddef>
// Layout inferido de 0x014756b8 y 0x01475b70; ARM64.
struct ReaderLayout {
    uint32_t size;   // +0x00
    uint32_t cursor; // +0x04
    const unsigned char* data; // +0x08
};
static_assert(offsetof(ReaderLayout, data) == 8);
// Reader_ReadBytes: copia si hay espacio; avanza cursor incluso ante fallo.
// Reader_ReadString: longitud uint32, bytes, límite de longitud 0x800.
