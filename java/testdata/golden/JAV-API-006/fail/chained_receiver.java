// java-kind: library

package com.example;

public class ChainedReceiver {
    public void run(Object holder) throws Exception {
        holder.getClass().getDeclaredField("name").setAccessible(true);
    }
}
