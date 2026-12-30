// java-kind: library

package com.example;

public class CompareJudged {
    private int major;
    private int minor;

    public int compare(CompareJudged other) {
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
