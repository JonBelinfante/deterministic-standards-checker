// java-kind: library

package com.example;

public class ThisField {
    private final Runtime runtime = Runtime.getRuntime();

    public void run() throws Exception {
        this.runtime.exec("ls");
    }
}
