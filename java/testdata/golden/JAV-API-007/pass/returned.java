// java-kind: library

package com.example;

import java.io.PrintStream;

public class Returned {
    public PrintStream standard() {
        return System.out;
    }

    public PrintStream errors() {
        return System.err;
    }
}
