// java-kind: application

package com.example;

public class ApplicationKind {
    public static void main(String[] args) {
        String label;
        switch (args.length) {
            case 1 -> label = "one";
            default -> label = "many";
        }
        System.out.println(label);
    }
}
