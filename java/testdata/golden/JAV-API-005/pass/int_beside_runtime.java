// java-kind: library

package com.example;

public class IntBesideRuntime {
    private final Runtime runtime = Runtime.getRuntime();
    private int count = 0;

    public void run(Shell shell) {
        count++;
        shell.exec("ls");
        runtime.availableProcessors();
    }
}
