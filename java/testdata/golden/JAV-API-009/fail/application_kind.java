// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        String name = args[0].toLowerCase();
        System.exit(name.length());
    }
}
