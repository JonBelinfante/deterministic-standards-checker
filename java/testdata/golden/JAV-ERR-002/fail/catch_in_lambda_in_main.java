// java-kind: application

package com.example;

public class CatchInLambdaInMain {
    public static void main(String[] args) {
        Runnable task = () -> {
            try {
                run();
            } catch (Exception e) {
                System.err.println("failed");
            }
        };
        task.run();
    }

    private static void run() {
    }
}
