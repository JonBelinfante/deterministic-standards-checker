// java-kind: library

package com.example;

public class VariableField {
    private final Runtime runtime = Runtime.getRuntime();

    public void run() throws Exception {
        runtime.exec("ls");
    }
}
