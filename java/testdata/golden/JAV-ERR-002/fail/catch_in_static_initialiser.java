// java-kind: application

package com.example;

public class CatchInStaticInitialiser {
    static {
        try {
            work();
        } catch (Exception e) {
            System.err.println("failed");
        }
    }

    public static void main(String[] args) {
    }

    private static void work() {
    }
}
