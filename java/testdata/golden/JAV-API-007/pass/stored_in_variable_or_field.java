// java-kind: library

package com.example;

import java.io.PrintStream;

public class StoredInVariableOrField {
    private final PrintStream err = System.err;

    public PrintStream run() {
        PrintStream out = System.out;
        return out;
    }
}
