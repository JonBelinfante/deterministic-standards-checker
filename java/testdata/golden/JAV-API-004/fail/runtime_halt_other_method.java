// java-kind: application

package com.example;

public class RuntimeHaltOtherMethod {
    public static void main(String[] args) {
        stop();
    }

    private static void stop() {
        Runtime.getRuntime().halt(1);
    }
}
