// java-kind: library

package com.example;

public class LocalClassNotCounted {
    String describe(int n) {
        class Helper {
            String help(int value) {
                if (value == 1) {
                    return "first";
                }
                if (value == 2) {
                    return "second";
                }
                return "other";
            }
        }
        String prefix = new Helper().help(n);
        if (n == 1) {
            return prefix;
        }
        if (n == 2) {
            return "two";
        }
        if (n == 3) {
            return "three";
        }
        return "many";
    }
}
