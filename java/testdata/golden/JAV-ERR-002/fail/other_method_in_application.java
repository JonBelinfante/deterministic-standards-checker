// java-kind: application

package com.example;

public class OtherMethodInApplication {
    public static void main(String[] args) {
        run();
    }

    private static void run() {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private static void work() {
    }
}
