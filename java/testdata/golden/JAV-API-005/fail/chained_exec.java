// java-kind: library

package com.example;

public class ChainedExec {
    public void run() throws Exception {
        Runtime.getRuntime().exec("ls -l");
    }
}
