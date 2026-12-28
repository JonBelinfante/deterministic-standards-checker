// java-kind: application

package com.example;

public class AnonymousArgumentOtherMethod {
    public static void main(String[] args) {
        launch();
    }

    private static void launch() {
        Thread worker = new Thread(() -> System.exit(0)) {
        };
        worker.start();
    }
}
