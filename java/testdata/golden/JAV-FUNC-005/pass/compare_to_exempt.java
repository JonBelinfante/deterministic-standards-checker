// java-kind: library

package com.example;

public class CompareToExempt implements Comparable<CompareToExempt> {
    private int major;
    private int minor;

    @Override
    public int compareTo(CompareToExempt other) {
        if (major < other.major) {
            return -1;
        }
        if (major > other.major) {
            return 1;
        }
        if (minor < other.minor) {
            return -1;
        }
        if (minor > other.minor) {
            return 1;
        }
        return 0;
    }
}
