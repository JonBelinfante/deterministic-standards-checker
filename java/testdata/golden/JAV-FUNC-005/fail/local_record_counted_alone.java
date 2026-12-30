// java-kind: library

package com.example;

public class LocalRecordCountedAlone {
    String describe(int n) {
        record Helper(int value) {
            String help() {
                if (value == 1) {
                    return "one";
                }
                if (value == 2) {
                    return "two";
                }
                if (value == 3) {
                    return "three";
                }
                if (value == 4) {
                    return "four";
                }
                return "many";
            }
        }
        return new Helper(n).help();
    }
}
