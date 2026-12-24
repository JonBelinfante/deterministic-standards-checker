// java-kind: library

package com.example;

public class VariableLocal {
    public void run() throws Exception {
        Runtime runtime = Runtime.getRuntime();
        runtime.exec("ls");
    }
}
