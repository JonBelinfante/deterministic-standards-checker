// java-kind: library

package com.example;

public class NotAConcatenation {
    private static final String GREETING = "hello %s";

    public String run(boolean flag, int count) {
        String first = String.format(getFormat(), count);
        String second = String.format(flag ? "a %s" : "b %s", count);
        String third = String.format(GREETING, count);
        String fourth = String.format(Messages.GREETING, count);
        return first + second + third + fourth;
    }

    private String getFormat() {
        return "%d";
    }

    private static final class Messages {
        static final String GREETING = "hi %s";
    }
}
