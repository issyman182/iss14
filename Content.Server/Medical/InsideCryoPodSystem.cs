using Content.Shared.Bed.Sleep; // Shitmed Change
using Content.Shared.Medical.Cryogenics;

namespace Content.Server.Medical
{
    public sealed partial class CryoPodSystem
    {
        public override void InitializeInsideCryoPod()
        {
            base.InitializeInsideCryoPod();
            // Shitmed Change Start
            SubscribeLocalEvent<InsideCryoPodComponent, ComponentInit>(OnComponentInit);
            SubscribeLocalEvent<InsideCryoPodComponent, ComponentRemove>(OnComponentRemove);
        }

        private void OnComponentInit(EntityUid uid, InsideCryoPodComponent component, ComponentInit args)
        {
            _actionsSystem.AddAction(uid, ref component.SleepAction, SleepingSystem.SleepActionId, uid);
        }

        private void OnComponentRemove(EntityUid uid, InsideCryoPodComponent component, ComponentRemove args)
        {
            _actionsSystem.RemoveAction(uid, component.SleepAction);
            _sleepingSystem.TryWaking(uid);
        }
        // Shitmed Change End
    }
}
