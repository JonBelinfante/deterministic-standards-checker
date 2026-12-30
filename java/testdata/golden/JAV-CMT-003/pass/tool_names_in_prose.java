// java-kind: library

package com.example;

/** Holder. */
public class ToolNamesInProse {
    /** Runs. */
    public void run() {
        // Checkstyle and PMD run in the build.
        prepare();
        // Sonar reports are on the build server.
        process();
        // The formatter keeps this layout.
        finish();
    }
}
