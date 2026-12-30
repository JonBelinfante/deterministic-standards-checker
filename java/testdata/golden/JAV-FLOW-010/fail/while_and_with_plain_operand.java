// java-kind: library

package com.example;

public abstract class WhileAndWithPlainOperand {
    abstract String next();

    abstract void step();

    void run(boolean ready) {
        String line;
        while ((line = next()) != null && ready) {
            step();
        }
    }
}
