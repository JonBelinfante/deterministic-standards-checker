// java-kind: library

package com.example;

public class UsedInOtherType {
    private int secret;

    static class Reader {
        int read(UsedInOtherType holder) {
            return holder.secret;
        }
    }
}
