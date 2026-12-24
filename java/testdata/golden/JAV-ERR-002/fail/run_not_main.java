// java-kind: application

package com.example;

public class RunNotMain {
    public static void main(String[] args) {
        run(args);
    }

    public static void run(String[] a) {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private static void work() {
    }
}
