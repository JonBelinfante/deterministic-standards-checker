// java-kind: library

package com.example;

public abstract class ReadIdiomInConditional {
    abstract String next();

    String run() {
        String line;
        return ((line = next()) != null) ? line : "";
    }
}
