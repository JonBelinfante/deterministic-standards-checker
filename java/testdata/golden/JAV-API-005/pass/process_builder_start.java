// java-kind: library

package com.example;

public class ProcessBuilderStart {
    public void run() throws Exception {
        new ProcessBuilder("ls", "-l").start();
    }
}
