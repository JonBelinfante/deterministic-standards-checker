// java-kind: library

package com.example;

public class LocalClassCountedAlone {
    String describe(int n) {
        class Helper {
            String help(int value) {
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
        return new Helper().help(n);
    }
}
