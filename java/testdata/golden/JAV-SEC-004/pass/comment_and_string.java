// java-kind: library

package com.example;

public class CommentAndString {
    // Not statement.executeQuery("SELECT 1 WHERE id = " + id).
    /* Nor connection.prepareStatement("SELECT 1 WHERE id = " + id). */
    public String text() {
        return "connection.prepareStatement(\"SELECT 1 WHERE id = \" + id)";
    }
}
