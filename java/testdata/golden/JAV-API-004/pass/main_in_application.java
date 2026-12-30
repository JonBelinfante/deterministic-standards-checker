// java-kind: application

package com.example;

public class MainInApplication {
    public static void main(String[] args) {
        if (args.length == 0) {
            System.exit(2);
        }
        try {
            Runtime.getRuntime().exit(1);
        } finally {
            Runtime.getRuntime().halt(3);
        }
    }
}
