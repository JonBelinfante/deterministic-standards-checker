// java-kind: library

package com.example;

public class FormattedReceivers {
    private static final String GREETING = "hello %s";

    public String run(String name, String pattern, int count) {
        String first = "user %s".formatted(name);
        String second = GREETING.formatted(name);
        String third = pattern.formatted(name);
        String fourth = ("a " + GREETING).formatted(name);
        String fifth = "a " + name.formatted(count);
        return first + second + third + fourth + fifth;
    }
}
