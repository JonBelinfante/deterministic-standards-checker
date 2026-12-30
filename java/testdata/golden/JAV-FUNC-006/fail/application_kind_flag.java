// java-kind: application

package com.example;

public class ApplicationKindFlag {
    public static void main(String[] args) {
        render(args.length > 0);
    }

    static void render(boolean compact) {
        if (compact) {
            step();
        }
    }

    static void step() {
    }
}
