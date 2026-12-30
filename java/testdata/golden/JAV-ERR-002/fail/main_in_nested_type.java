// java-kind: application

package com.example;

public class MainInNestedType {
    public static void main(String[] args) {
    }

    private static class Helper {
        public static void main(String[] args) {
            try {
                run();
            } catch (Exception e) {
                System.err.println("failed");
            }
        }

        private static void run() {
        }
    }
}
