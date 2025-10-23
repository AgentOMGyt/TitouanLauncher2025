import javax.swing.*;
import java.awt.*;
import java.util.UUID;

/**
 * Microsoft Minecraft Launcher Simulé - 2025
 * Version corrigée pour compiler sans erreur.
 */
public class MicrosoftMinecraftLauncherSimulated {

    // Classe pour stocker les infos de session
    static class MinecraftSession {
        String token;
        UUID uuid;
        String username;
    }

    public static void main(String[] args) {
        SwingUtilities.invokeLater(MicrosoftMinecraftLauncherSimulated::createGUI);
    }

    private static void createGUI() {
        JFrame frame = new JFrame("Titouan Minecraft Launcher");
        frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        frame.setSize(450, 250);
        frame.setLayout(new GridBagLayout());
        GridBagConstraints c = new GridBagConstraints();

        JLabel statusLabel = new JLabel("Status: Not connected");
        JButton loginButton = new JButton("Login Microsoft");
        JButton launchButton = new JButton("Launch Minecraft");

        c.gridx = 0;
        c.gridy = 0;
        c.gridwidth = 2;
        c.insets = new Insets(10, 10, 10, 10);
        frame.add(statusLabel, c);

        c.gridy = 1;
        c.gridwidth = 1;
        frame.add(loginButton, c);

        c.gridx = 1;
        frame.add(launchButton, c);

        // Session simulée
        MinecraftSession session = new MinecraftSession();

        // Bouton Login Microsoft simulé
        loginButton.addActionListener(e -> {
            statusLabel.setText("Status: Connected!");
            session.token = "FAKE_MINECRAFT_TOKEN";
            session.username = "TitouanTest";
            session.uuid = UUID.randomUUID();

            System.out.println("=== Simulated Login ===");
            System.out.println("Pseudo : " + session.username);
            System.out.println("UUID : " + session.uuid);
            System.out.println("Token : " + session.token);
            System.out.println("=======================");
        });

        // Bouton Launch Minecraft simulé
        launchButton.addActionListener(e -> {
            if (session.token == null) {
                JOptionPane.showMessageDialog(frame, "Please login first!");
                return;
            }

            System.out.println("=== Simulated Minecraft Launch ===");
            System.out.println("--username " + session.username);
            System.out.println("--uuid " + session.uuid);
            System.out.println("--accessToken " + session.token);
            System.out.println("=================================");

            JOptionPane.showMessageDialog(frame, "Minecraft launch simulated!\nCheck console for arguments.");
        });

        frame.setVisible(true);
    }
}
