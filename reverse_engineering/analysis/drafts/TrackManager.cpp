// Modelo semántico ilustrativo; NO es el código fuente recuperado ni un layout ABI.
#include <cstdint>
#include <string>
#include <vector>
struct TrackDescView {
    std::string name; // observado en +0x48
    // ID: handle observado en +0x30; su resolución modifica el handle.
};
struct TrackManagerView {
    TrackDescView* selected = nullptr;
    std::vector<TrackDescView*> tracks;
    // 0x0152305c
    TrackDescView* findByName(const char* name) const {
        for (auto* track : tracks)
            if (track->name == name) return track;
        return nullptr;
    }
    // 0x01522f94
    bool selectByName(const char* name) {
        auto* track = findByName(name);
        if (!track) return false;
        selected = track;
        return true;
    }
};
