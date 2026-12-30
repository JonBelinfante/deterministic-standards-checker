// java-kind: library

package com.example;

public class ThisOtherField {
    private final Runtime runtime = Runtime.getRuntime();
    private final String name = "n";
    private final Worker other = null;

    public void run() {
        this.name.length();
        this.other.run();
        this.runtime.availableProcessors();
    }
}
