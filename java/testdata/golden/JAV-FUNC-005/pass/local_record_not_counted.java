// java-kind: library

package com.example;

public class LocalRecordNotCounted {
    String describe(int n) {
        record Helper(int value) {
            String help() {
                if (value == 1) {
                    return "first";
                }
                if (value == 2) {
                    return "second";
                }
                return "other";
            }
        }
        String prefix = new Helper(n).help();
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
