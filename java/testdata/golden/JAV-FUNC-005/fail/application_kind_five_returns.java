// java-kind: application

package com.example;

public class ApplicationKindFiveReturns {
    public static void main(String[] args) {
        describe(args.length);
    }

    static String describe(int n) {
        if (n == 1) {
            return "one";
        }
        if (n == 2) {
            return "two";
        }
        if (n == 3) {
            return "three";
        }
        if (n == 4) {
            return "four";
        }
        return "many";
    }
}
