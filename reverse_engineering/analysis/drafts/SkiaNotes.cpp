// Reconstrucciones conceptuales, no código original ni reemplazo ABI.
#include <cmath>
#include <algorithm>

// FUN_0182044c: raíces reales estrictamente dentro de (0,1).
// Modelo para entradas finitas; no replica exactamente el redondeo de ARM64.
int FindUnitQuadraticRoots(float a, float b, float c, float roots[2]) {
    int count = 0;
    auto add = [&](float t) { if (t > 0 && t < 1) roots[count++] = t; };
    if (a == 0) { if (b != 0) add(-c/b); return count; }
    float d = b*b - 4*a*c;
    if (!(d >= 0)) return 0;
    float q = -0.5f * (b + std::copysign(std::sqrt(d), b));
    add(q/a);
    if (q != 0) add(c/q);
    if (count == 2) {
        if (roots[0] > roots[1]) std::swap(roots[0], roots[1]);
        if (roots[0] == roots[1]) --count;
    }
    return count;
}
