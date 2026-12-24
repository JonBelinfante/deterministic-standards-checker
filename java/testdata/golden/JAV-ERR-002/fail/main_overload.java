// java-kind: application

package com.example;

public class MainOverload {
    public static void main(String[] args) {
        main("first");
    }

    public static void main(String name) {
        try {
            run();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    private static void run() {
    }
}
