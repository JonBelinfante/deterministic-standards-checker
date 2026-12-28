// java-kind: library

package com.example;

public class FirstArgumentIsFormat {
    private String pattern;

    public String run(String name) {
        String first = String.format(this.pattern, "x" + name);
        String second = String.format(Messages.GREETING, "x" + name);
        String third = String.format(new Foo(), "x" + name);
        return first + second + third;
    }

    private static final class Messages {
        static final String GREETING = "hi %s";
    }

    private static final class Foo {
    }
}
