using Content.Client.Gameplay;
using Content.Client.Ghost;
using Content.Client.UserInterface.Systems.Gameplay;
using Content.Client.UserInterface.Systems.Ghost.Controls;
using Content.Client.UserInterface.Systems.Ghost.Widgets;
using Content.Shared.Ghost.Components;
using Content.Shared.Ghost.Systems;
using Robust.Client.UserInterface;
using Robust.Client.UserInterface.Controllers;
using Robust.Shared.Timing;

namespace Content.Client.UserInterface.Systems.Ghost;

// TODO hud refactor BEFORE MERGE fix ghost gui being too far up
public sealed partial class GhostUIController : UIController, IOnSystemChanged<GhostSystem>
{
    [Dependency] private IEntityNetworkManager _net = default!;
    [Dependency] private IGameTiming _timing = default!;

    [UISystemDependency] private readonly GhostSystem? _system = default;

    private GhostGui? Gui => UIManager.GetActiveUIWidgetOrNull<GhostGui>();
    private StragglerWarningWindow? _stragglerWarning;

    public override void Initialize()
    {
        base.Initialize();

        var gameplayStateLoad = UIManager.GetUIController<GameplayStateLoadController>();
        gameplayStateLoad.OnScreenLoad += OnScreenLoad;
        gameplayStateLoad.OnScreenUnload += OnScreenUnload;
    }

    private void OnScreenLoad()
    {
        LoadGui();
    }

    private void OnScreenUnload()
    {
        UnloadGui();
    }

    public void OnSystemLoaded(GhostSystem system)
    {
        system.PlayerRemoved += OnPlayerRemoved;
        system.PlayerUpdated += OnPlayerUpdated;
        system.NewLifeUpdated += OnNewLifeUpdated; // iss14 fix
        system.PlayerAttached += OnPlayerAttached;
        system.PlayerDetached += OnPlayerDetached;
        system.GhostWarpsResponse += OnWarpsResponse;
        system.GhostnadoResponse += OnGhostnadoResponse;
        system.GhostRoleCountUpdated += OnRoleCountUpdated;
    }

    public void OnSystemUnloaded(GhostSystem system)
    {
        system.PlayerRemoved -= OnPlayerRemoved;
        system.PlayerUpdated -= OnPlayerUpdated;
        system.NewLifeUpdated -= OnNewLifeUpdated; // iss14 fix
        system.PlayerAttached -= OnPlayerAttached;
        system.PlayerDetached -= OnPlayerDetached;
        system.GhostWarpsResponse -= OnWarpsResponse;
        system.GhostnadoResponse -= OnGhostnadoResponse;
        system.GhostRoleCountUpdated -= OnRoleCountUpdated;
    }

    private void OnWindowOpened()
    {
        OnGhostnado(false);
    }

    public void UpdateGui()
    {
        if (Gui == null)
        {
            return;
        }

        Gui.Visible = _system?.IsGhost ?? false;
        Gui.Update(_system?.AvailableGhostRoleCount, _system?.Player?.CanReturnToBody, BuildNewLifeInfo());
    }

    private GhostNewLifeInfo BuildNewLifeInfo()
    {
        var ghost = _system?.Player;
        // Hidden when feature off / no lives left (server reports remaining == 0 in those cases).
        if (ghost == null || ghost.NewLivesRemaining == 0)
            return new GhostNewLifeInfo { Show = false };

        var info = new GhostNewLifeInfo { Show = true };
        var remainingText = ghost.NewLivesRemaining < 0
            ? string.Empty
            : $" ({ghost.NewLivesRemaining})";

        var cooldownLeft = ghost.NewLifeEligibleTime - _timing.CurTime;
        if (cooldownLeft > TimeSpan.Zero)
        {
            info.Enabled = false;
            info.Text = Loc.GetString("new-life-button-cooldown", ("seconds", (int) Math.Ceiling(cooldownLeft.TotalSeconds)));
        }
        else if (!ghost.NewLifeAllowed)
        {
            info.Enabled = false;
            info.Text = Loc.GetString("new-life-button-blocked");
        }
        else
        {
            info.Enabled = true;
            info.Text = Loc.GetString("new-life-button-ready") + remainingText;
        }

        return info;
    }

    private void OnPlayerRemoved(GhostComponent component)
    {
        Gui?.Hide();
    }

    private void OnPlayerUpdated(GhostComponent component)
    {
        UpdateGui();
    }

    // iss14 fix: per-second countdown tick only touches the New Life button instead of rebuilding the warp list.
    private void OnNewLifeUpdated(GhostComponent component)
    {
        Gui?.UpdateNewLife(BuildNewLifeInfo());
    }

    private void OnPlayerAttached(GhostComponent component)
    {
        if (Gui == null)
            return;

        Gui.Visible = true;
        UpdateGui();
    }

    private void OnPlayerDetached()
    {
        CloseStragglerWarning();
        Gui?.Hide();
    }

    private void OnWarpsResponse(GhostWarpsResponseEvent msg)
    {
        if (Gui?.TargetWindow is not { } window)
            return;

        window.UpdateWarps(msg.Warps);
        window.Populate();
    }

    private void OnGhostnadoResponse(GhostnadoResponseEvent msg)
    {
        Gui?.TargetWindow.UpdateGhostnadoButtons(msg.EntityFound);
    }

    private void OnRoleCountUpdated(GhostUpdateGhostRoleCountEvent msg)
    {
        UpdateGui();
    }

    private void OnWarpClicked(NetEntity player)
    {
        var msg = new GhostWarpToTargetRequestEvent(player);
        _net.SendSystemNetworkMessage(msg);
    }

    private void OnGhostnado(bool warp = true)
    {
        var msg = new GhostnadoRequestEvent(warp);
        _net.SendSystemNetworkMessage(msg);
    }

    private void OnWarpToRandomFollowedClicked(bool warp = true)
    {
        var msg = new WarpToRandomFollowedRequestEvent(warp);
        _net.SendSystemNetworkMessage(msg);
    }

    private void OnWarpToRandomClicked()
    {
        var msg = new WarpToRandomRequestEvent();
        _net.SendSystemNetworkMessage(msg);
    }

    public void LoadGui()
    {
        if (Gui == null)
            return;

        Gui.RequestWarpsPressed += RequestWarps;
        Gui.ReturnToBodyPressed += ReturnToBody;
        Gui.GhostRolesPressed += GhostRolesPressed;
        Gui.NewLifePressed += NewLife;
        Gui.StragglerPressed += Straggler;
        Gui.TargetWindow.WarpClicked += OnWarpClicked;
        Gui.TargetWindow.OnGhostnadoClicked += OnGhostnado;
        Gui.TargetWindow.OnWarpToRandomFollowedClicked += OnWarpToRandomFollowedClicked;
        Gui.TargetWindow.OnWarpToRandomClicked += OnWarpToRandomClicked;
        Gui.TargetWindow.OnOpen += OnWindowOpened;

        UpdateGui();
    }

    public void UnloadGui()
    {
        CloseStragglerWarning();

        if (Gui == null)
            return;

        Gui.RequestWarpsPressed -= RequestWarps;
        Gui.ReturnToBodyPressed -= ReturnToBody;
        Gui.GhostRolesPressed -= GhostRolesPressed;
        Gui.NewLifePressed -= NewLife;
        Gui.StragglerPressed -= Straggler;
        Gui.TargetWindow.WarpClicked -= OnWarpClicked;

        Gui.Hide();
    }

    private void ReturnToBody()
    {
        _system?.ReturnToBody();
    }

    private void NewLife()
    {
        _system?.RequestNewLife();
    }

    private void Straggler()
    {
        CloseStragglerWarning();
        _stragglerWarning = new StragglerWarningWindow();
        _stragglerWarning.Confirmed += ConfirmStraggler;
        _stragglerWarning.OpenCentered();
    }

    private void ConfirmStraggler()
    {
        _stragglerWarning = null;
        _system?.RequestStraggler();
    }

    private void CloseStragglerWarning()
    {
        _stragglerWarning?.Close();
        _stragglerWarning = null;
    }

    private void RequestWarps()
    {
        _system?.RequestWarps();
        Gui?.TargetWindow.Populate();
        Gui?.TargetWindow.OpenCentered();
    }

    private void GhostRolesPressed()
    {
        _system?.OpenGhostRoles();
    }
}
