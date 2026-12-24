// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        System.out.println(pick(args.length));
    }

    static int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            default -> {
                return 0;
            }
        }
    }
}
