// java-kind: library

package com.example;

public class TwoFindings {
    public void run() throws Exception {
        Runtime runtime = Runtime.getRuntime();
        runtime.exec("ls");
        Runtime.getRuntime().exec("pwd");
    }
}
