// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        Object value = args.length;
        if (value instanceof String) {
            step();
        } else if (value instanceof Integer) {
            step();
        } else if (value instanceof Long) {
            step();
        }
    }

    static void step() {
    }
}
