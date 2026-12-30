// java-kind: library

package com.example;

public class OtherCalls {
    public void run(Shell shell, Runtime runtime) {
        shell.exec("ls");
        exec("pwd");
        runtime.availableProcessors();
        Runtime.getRuntime().gc();
    }

    private void exec(String command) {
    }
}
