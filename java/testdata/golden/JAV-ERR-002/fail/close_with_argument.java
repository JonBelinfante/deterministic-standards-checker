// java-kind: library

package com.example;

public class CloseWithArgument {
    public void run(Channel channel) {
        try {
            channel.close(true);
        } catch (Exception e) {
            System.err.println("not closed");
        }
    }
}
