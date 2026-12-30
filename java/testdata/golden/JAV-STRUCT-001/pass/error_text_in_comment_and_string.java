// java-kind: library

package com.example;

public class ErrorTextInCommentAndString {
    // int broken = ;
    /* } } } */
    String text = "} { int = ;";
    String block = """
        class {
        """;
}
