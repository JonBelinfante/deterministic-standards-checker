// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        String line = String.format("user " + args[0]);
        System.exit(line.length());
    }
}
