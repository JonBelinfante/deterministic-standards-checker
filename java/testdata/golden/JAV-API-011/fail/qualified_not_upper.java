// java-kind: library

package com.example;

public class QualifiedNotUpper {
    public String run(int count) {
        return String.format(Messages.greeting + " %s", count);
    }

    private static final class Messages {
        static final String greeting = "hello";
    }
}
