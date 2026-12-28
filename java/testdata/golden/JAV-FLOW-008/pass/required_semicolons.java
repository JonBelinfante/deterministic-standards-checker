// java-kind: library

package com.example;

public class RequiredSemicolons {
    private final int[] numbers = {1, 2};
    private final Runnable task = () -> {
    };
    private final Runnable other = new Runnable() {
        @Override
        public void run() {
        }
    };

    interface Shape {
        int area();
    }

    abstract static class Base {
        abstract int size();
    }

    int pick(int mode) {
        int value = switch (mode) {
            case 1 -> 10;
            default -> 20;
        };
        do {
            value++;
        } while (value < 5);
        String text = "a;;b";
        char mark = ';';
        // a stray ;; in a comment
        return value;
    }
}
