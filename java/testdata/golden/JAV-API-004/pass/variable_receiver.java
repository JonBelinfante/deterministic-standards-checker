// java-kind: library

package com.example;

public class VariableReceiver {
    public void run(Runtime runtime) {
        runtime.exit(1);
        runtime.halt(2);
    }
}
