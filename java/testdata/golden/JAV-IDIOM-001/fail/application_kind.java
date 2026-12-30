// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        switch (args.length) {
            case 1:
                step();
                break;
            default:
                step();
        }
    }

    static void step() {
    }
}
