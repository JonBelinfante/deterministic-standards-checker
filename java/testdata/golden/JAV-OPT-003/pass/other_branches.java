// java-kind: library

package com.example;

public class OtherBranches {
    public String trimmed(String name, String fallback) {
        return name != null ? name.trim() : fallback;
    }

    public String trimmedWhenSet(String name, String fallback) {
        return name == null ? fallback : name.trim();
    }

    public String enabledName(String name, boolean enabled, String fallback) {
        return name != null && enabled ? name : fallback;
    }
}
