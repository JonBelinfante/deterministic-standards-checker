// java-kind: library

package com.example;

public class ConstantsOnly {
    private static final String GREETING = "hello";
    private static final String SEPARATOR = ": ";

    public String run(int count) {
        String first = String.format("a " + "b %s", count);
        String second = String.format(GREETING + " %s", count);
        String third = String.format(Messages.GREETING + " %s", count);
        String fourth = String.format(GREETING + SEPARATOR + "%s", count);
        String fifth = String.format(Messages.GREETING + Messages.MAX_SIZE, count);
        return first + second + third + fourth + fifth;
    }

    private static final class Messages {
        static final String GREETING = "hi";
        static final String MAX_SIZE = "10";
    }
}
