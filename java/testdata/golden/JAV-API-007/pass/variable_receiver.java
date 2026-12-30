// java-kind: library

package com.example;

import java.io.PrintStream;

public class VariableReceiver {
    private final PrintStream out;

    public VariableReceiver(PrintStream out) {
        this.out = out;
    }

    public void run(String text) {
        out.println(text);
        this.out.println(text);
    }
}
