// java-kind: library

package com.example;

public class ChainedAfterExec {
    public void run() throws Exception {
        Runtime.getRuntime().exec("ls").waitFor();
    }
}
